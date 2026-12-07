from pathlib import Path

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parent
ITERATION_LIMIT = 100
CONVERGENCE_TOLERANCE = 1e-10


def normalize(scores):
    total = sum(scores.values())
    if total == 0:
        return {node: 0.0 for node in scores}
    return {node: score / total for node, score in scores.items()}


def weighted_hits(edges, accounts, categories):
    edges = edges.copy()
    edges['weight'] = pd.to_numeric(edges['weight'], errors='raise')
    if (edges['weight'] < 0).any():
        raise ValueError('Edge weights must be non-negative.')

    graph = nx.from_pandas_edgelist(
        edges,
        source='account',
        target='category',
        edge_attr='weight',
        create_using=nx.DiGraph(),
    )
    graph.add_nodes_from(accounts)
    graph.add_nodes_from(categories)

    incident_weight = dict.fromkeys(graph, 0.0)
    zero_weight_edge_count = dict.fromkeys(graph, 0)
    zero_weight_edges = []
    for account, category, data in graph.edges(data=True):
        weight = float(data['weight'])
        incident_weight[account] += weight
        incident_weight[category] += weight
        if weight == 0:
            zero_weight_edges.append((account, category))
            zero_weight_edge_count[account] += 1
            zero_weight_edge_count[category] += 1

    isolated_nodes = [node for node in graph if graph.degree(node) == 0]
    zero_weight_nodes = [
        node for node, weight in incident_weight.items() if weight == 0
    ]
    result = {
        'graph': graph,
        'hubs': None,
        'authorities': None,
        'iterations': 0,
        'isolated_nodes': isolated_nodes,
        'zero_weight_nodes': zero_weight_nodes,
        'zero_weight_edges': zero_weight_edges,
        'incident_weight': incident_weight,
        'zero_weight_edge_count': zero_weight_edge_count,
        'skip_reason': None,
    }

    if graph.number_of_edges() == 0:
        result['skip_reason'] = 'graph has no edges'
        return result
    if not accounts or not categories:
        result['skip_reason'] = 'graph is missing account or category nodes'
        return result
    if sum(data['weight'] for _, _, data in graph.edges(data=True)) == 0:
        result['skip_reason'] = 'graph has no positive-weight edges'
        return result

    hubs = {account: 1.0 / len(accounts) for account in accounts}
    authorities = {
        category: 1.0 / len(categories) for category in categories
    }
    for iteration in range(1, ITERATION_LIMIT + 1):
        new_authorities = normalize({
            category: sum(
                hubs[account] * data['weight']
                for account, _, data in graph.in_edges(category, data=True)
            )
            for category in categories
        })
        new_hubs = normalize({
            account: sum(
                new_authorities[category] * data['weight']
                for _, category, data in graph.out_edges(account, data=True)
            )
            for account in accounts
        })
        difference = max(
            [abs(new_authorities[node] - authorities[node])
             for node in categories]
            + [abs(new_hubs[node] - hubs[node]) for node in accounts]
        )
        authorities, hubs = new_authorities, new_hubs
        if difference < CONVERGENCE_TOLERANCE:
            break

    result.update({
        'hubs': hubs,
        'authorities': authorities,
        'iterations': iteration,
    })
    return result


def load_inputs():
    nodes = pd.read_csv(PROJECT_DIR / 'nodes.csv')
    accounts = nodes.loc[
        nodes['node_type'] == 'account', 'node_id'
    ].tolist()
    categories = nodes.loc[
        nodes['node_type'] == 'category', 'node_id'
    ].tolist()
    node_types = nodes.set_index('node_id')['node_type'].to_dict()
    edge_sets = {
        'before': pd.read_csv(PROJECT_DIR / 'edges_complete.csv'),
        'after': pd.read_csv(PROJECT_DIR / 'edges_followup.csv'),
    }
    return nodes, accounts, categories, node_types, edge_sets


def build_comparison(edge_sets, results, categories, node_types):
    comparison = pd.DataFrame({'category': categories})
    diagnostic_rows = []

    for name, edges in edge_sets.items():
        result = results[name]
        weighted_degree = (
            edges.groupby('category')['weight']
            .sum()
            .reindex(categories, fill_value=0)
        )
        comparison[f'{name}_pick_count'] = weighted_degree.values
        comparison[f'{name}_weighted_degree_rank'] = weighted_degree.rank(
            method='min', ascending=False
        ).astype(int).values

        authorities = result['authorities']
        if authorities is None:
            comparison[f'{name}_authority_score'] = pd.NA
            comparison[f'{name}_authority_rank'] = pd.NA
        else:
            scores = pd.Series(authorities).reindex(categories)
            comparison[f'{name}_authority_score'] = scores.values
            comparison[f'{name}_authority_rank'] = scores.rank(
                method='min', ascending=False
            ).astype(int).values

        diagnostic_rows.extend(
            {
                'dataset': name,
                'node': node,
                'node_type': node_types[node],
                'isolated': node in result['isolated_nodes'],
                'incident_weight': result['incident_weight'][node],
                'zero_weight_edge_count': result['zero_weight_edge_count'][node],
            }
            for node in result['graph']
        )

    before_authority = results['before']['authorities']
    after_authority = results['after']['authorities']
    if before_authority is not None and after_authority is not None:
        comparison['authority_score_change'] = [
            after_authority[category] - before_authority[category]
            for category in categories
        ]
        comparison['authority_rank_change'] = (
            comparison['before_authority_rank']
            - comparison['after_authority_rank']
        )
    else:
        comparison['authority_score_change'] = pd.NA
        comparison['authority_rank_change'] = pd.NA

    comparison = comparison.sort_values(
        ['after_authority_rank', 'after_weighted_degree_rank', 'category'],
        na_position='last',
    )
    return comparison, pd.DataFrame(diagnostic_rows)


def report_graph_status(results):
    for name, result in results.items():
        print(f"{name.upper()} edges: {result['graph'].number_of_edges()}")
        print(f"{name.upper()} isolated nodes: {result['isolated_nodes']}")
        print(f"{name.upper()} zero-weight nodes: {result['zero_weight_nodes']}")
        print(f"{name.upper()} zero-weight edges: {result['zero_weight_edges']}")
        if result['skip_reason']:
            print(f"{name.upper()} HITS skipped: {result['skip_reason']}")
        else:
            print(f"{name.upper()} HITS iterations: {result['iterations']}")


def report_ranking_finding(comparison, results):
    before_authorities = results['before']['authorities']
    after_authorities = results['after']['authorities']
    if before_authorities is None or after_authorities is None:
        if results['after']['skip_reason']:
            print(
                'No before/after authority comparison: follow-up HITS was '
                f"skipped because {results['after']['skip_reason']}."
            )
        return

    before_top = comparison.loc[
        comparison['before_authority_rank'] == 1, 'category'
    ].tolist()
    after_top = comparison.loc[
        comparison['after_authority_rank'] == 1, 'category'
    ].tolist()
    print(f"Top authority before: {before_top}")
    print(f"Top authority after: {after_top}")

    ranked = comparison.set_index('category')
    authority_ranks = ranked['after_authority_rank']
    degree_ranks = ranked['after_weighted_degree_rank']
    rank_gaps = (authority_ranks - degree_ranks).abs()
    if rank_gaps.max() == 0:
        print(
            'Finding: follow-up HITS and weighted-degree rankings are '
            'identical; weighted degree is sufficient.'
        )
        return

    category = rank_gaps.idxmax()
    authority_top_three = set(authority_ranks.nsmallest(3).index)
    degree_top_three = set(degree_ranks.nsmallest(3).index)
    if authority_top_three != degree_top_three:
        print(
            'Finding: HITS changes the top-three categories compared '
            'with weighted degree.'
        )
    else:
        print(
            'Finding: the top-three categories match; HITS changes '
            'some lower ranks compared with weighted degree.'
        )
    print(
        f"Largest rank difference: {category!r} is HITS rank "
        f"{int(authority_ranks[category])} vs. weighted-degree rank "
        f"{int(degree_ranks[category])}."
    )

    after_graph = results['after']['graph']
    after_hubs = results['after']['hubs']
    contributions = sorted(
        (
            (
                account,
                data['weight'],
                after_hubs[account],
                data['weight'] * after_hubs[account],
            )
            for account, _, data in after_graph.in_edges(
                category, data=True
            )
        ),
        key=lambda item: item[3],
        reverse=True,
    )[:3]
    print(
        'Largest authority contributions '
        '(account, edge weight, hub score, weighted contribution): '
        f'{contributions}'
    )
    print(
        'HITS reweights each category count by the hub scores of its '
        'connected accounts; higher-scoring shared accounts contribute '
        'more to authority.'
    )


def build_layout(accounts, categories):
    layout_graph = nx.Graph()
    layout_graph.add_nodes_from(accounts)
    layout_graph.add_nodes_from(categories)
    positions = nx.bipartite_layout(
        layout_graph,
        accounts,
        align='vertical',
        scale=2,
    )
    return {
        node: (x * 0.65, y) for node, (x, y) in positions.items()
    }


def save_graph_image(name, result, accounts, categories, positions):
    graph = result['graph']
    hubs = result['hubs'] or {}
    authorities = result['authorities'] or {}
    if result['skip_reason']:
        account_labels = {
            node: f"{node}\nHub: skipped" for node in accounts
        }
        category_labels = {
            node: f"{node}\nAuthority: skipped" for node in categories
        }
    else:
        account_labels = {
            node: f"{node}\nHub: {hubs.get(node, 0.0):.6f}"
            for node in accounts
        }
        category_labels = {
            node: f"{node}\nAuthority: {authorities.get(node, 0.0):.6f}"
            for node in categories
        }

    highlighted_nodes = set()
    if authorities:
        best_authority = max(authorities.values())
        highlighted_nodes = {
            node for node, score in authorities.items()
            if score == best_authority
        }

    plt.figure(figsize=(16, 24))
    nx.draw(
        graph,
        positions,
        with_labels=False,
        node_color=[
            'green' if node in highlighted_nodes else 'lightblue'
            for node in graph.nodes
        ],
        node_size=1800,
        edge_color='gray',
        arrows=True,
        arrowsize=12,
    )
    for labels, alignment in (
        (account_labels, 'left'),
        (category_labels, 'right'),
    ):
        nx.draw_networkx_labels(
            graph,
            positions,
            labels=labels,
            font_size=9,
            font_weight='bold',
            horizontalalignment=alignment,
        )

    plt.title(f"{name.title()} graph")
    image_path = PROJECT_DIR / f'graph_{name}.png'
    plt.savefig(image_path, dpi=200, bbox_inches='tight')
    plt.close()
    print(f"{name.title()} graph image: {image_path}")


def main():
    _, accounts, categories, node_types, edge_sets = load_inputs()
    results = {
        name: weighted_hits(edges, accounts, categories)
        for name, edges in edge_sets.items()
    }
    report_graph_status(results)

    comparison, diagnostics = build_comparison(
        edge_sets, results, categories, node_types
    )
    comparison_path = PROJECT_DIR / 'hits_comparison.csv'
    diagnostics_path = PROJECT_DIR / 'hits_node_diagnostics.csv'
    comparison.to_csv(comparison_path, index=False)
    diagnostics.to_csv(diagnostics_path, index=False)
    print(f"Comparison report: {comparison_path}")
    print(f"Node diagnostics: {diagnostics_path}")
    report_ranking_finding(comparison, results)

    positions = build_layout(accounts, categories)
    for name, result in results.items():
        save_graph_image(name, result, accounts, categories, positions)


if __name__ == '__main__':
    main()
